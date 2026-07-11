# Nova 🤖📚

Nova es una mini IA local, escrita en Python puro, que actúa como
compañera de estudio: gestiona flashcards, hábitos de estudio, sesiones
de estudio y una calculadora — todo **100% local, sin API externa, sin
clave y sin conexión a internet**.

Nova no usa un modelo de lenguaje. Funciona por **reglas**: un motor de
detección de intención por puntuación de palabras clave y patrones de
regex decide qué quiere el usuario, y un agente despacha esa intención
a la herramienta correspondiente.

## Características

- 🗓️ Fecha y hora actual
- 🧮 Calculadora segura (sin `eval` de builtins peligrosos)
- 🗂️ Flashcards organizadas por mazos (crear, listar, quiz, revelar respuesta)
- ✅ Seguimiento de hábitos con cálculo de racha de días consecutivos
- ⏱️ Registro de sesiones de estudio y resumen de minutos por materia
- 💡 Consejos de estudio aleatorios
- 💾 Persistencia local en `study.json` (tus datos nunca salen de tu máquina)
- 🧩 Arquitectura modular: agregar una herramienta nueva no requiere tocar el resto del código
- ✅ Suite de pruebas con `unittest` (sin dependencias adicionales)

## Estructura del proyecto

```
nova/
├── main.py            # Interfaz de consola (input/print), sin lógica de IA
├── agent.py           # Clase Agent: historial, extracción de slots, despacho
├── intents.py         # Motor de detección de intención por puntuación
├── tools.py           # Las 12 herramientas (flashcards, hábitos, estudio, etc.)
├── prompts.py         # Mensajes fijos de personalidad
├── storage.py         # Persistencia en study.json (patrón singleton)
├── config.py          # Rutas, nombre del asistente, constantes
├── requirements.txt   # Sin dependencias externas
├── LICENSE             # MIT
├── .gitignore
├── study.json          # (generado en tiempo de ejecución, ignorado por git)
├── nova.log             # (generado en tiempo de ejecución, ignorado por git)
└── tests/
    ├── __init__.py
    ├── test_tools.py    # Pruebas de calculadora, flashcards, hábitos, sesiones
    ├── test_intents.py  # Pruebas de detección de intención
    └── test_agent.py    # Pruebas de extracción de slots del agente
```

## Instalación

Nova no tiene dependencias externas — solo necesitas Python 3.8 o superior.

```bash
git clone <url-de-tu-repositorio>
cd nova
python3 main.py
```

## Ejemplos de uso

```
¡Hola! Soy Nova 🤖📚, tu compañera de estudio local.
Puedo ayudarte con flashcards, hábitos de estudio, sesiones de estudio,
cálculos rápidos y más — todo sin conexión a internet.
Escribe 'ayuda' para ver lo que puedo hacer, o 'salir' para terminar.

Tú: ¿qué hora es?
Nova: Hoy es sábado 11 de julio de 2026, son las 04:45.

Tú: calcula 12 * (3 + 4)
Nova: El resultado es: 84

Tú: crea una flashcard: ¿capital de Francia? | París
Nova: Flashcard agregada al mazo 'general': ¿capital de Francia?

Tú: agrega una tarjeta de geografía: ¿capital de Perú? | Lima
Nova: Flashcard agregada al mazo 'geografía': ¿capital de Perú?

Tú: tarjetas de geografía
Nova: Flashcards del mazo 'geografía':
  1. ¿capital de Perú?

Tú: tómame un quiz de geografía
Nova: Pregunta (geografía): ¿capital de Perú?

Tú: cuál es la respuesta de Perú
Nova: Respuesta: Lima

Tú: crea el hábito ejercicio
Nova: Hábito 'ejercicio' creado. ¡A por ello!

Tú: hoy hice ejercicio
Nova: ¡Hábito 'ejercicio' marcado como hecho hoy! 🎉

Tú: hoy hice ejercicio
Nova: Ya habías marcado 'ejercicio' como hecho hoy. ¡Sigue así!

Tú: cuál es mi racha de ejercicio
Nova: Tu racha de 'ejercicio' es de 1 día consecutivo.

Tú: estudié matemáticas por 30 minutos
Nova: Registrado: 30 min de matemáticas.

Tú: resumen de estudio
Nova: Resumen de estudio (minutos por materia):
  matemáticas: 30 min

Tú: dame un tip para estudiar
Nova: Consejo de estudio: Haz preguntas de práctica en lugar de solo releer tus apuntes.

Tú: salir
¡Hasta luego! Nova sigue guardando tu progreso. 👋
```

Todo lo que crees (flashcards, hábitos, sesiones) se guarda automáticamente
en `study.json` y estará ahí la próxima vez que abras Nova.

## Cómo correr las pruebas

```bash
python3 -m unittest discover -s tests -v
```

Todas las pruebas usan un `study.json` temporal y aislado, así que nunca
tocan tus datos reales.

## Cómo agregar una herramienta nueva

Gracias a la arquitectura modular, agregar una herramienta nueva solo
requiere tres pasos, sin tocar nada más:

1. **`tools.py`** — escribe la función con type hints, docstring y
   manejo de errores:
   ```python
   def my_new_tool(param: str) -> str:
       """Descripción de lo que hace."""
       try:
           # ... lógica ...
           return "resultado"
       except Exception as exc:
           logger.error("Error en my_new_tool: %s", exc)
           return "No pude completar la acción."
   ```

2. **`intents.py`** — registra la intención dentro de `setup_default_intents()`:
   ```python
   register_intent(
       "my_new_intent",
       keywords=["frase clave", "otra frase"],
       patterns=[r"regex opcional"],
   )
   ```

3. **`agent.py`** — agrega el handler al diccionario `self._handlers` en
   `Agent.__init__` y su método correspondiente:
   ```python
   self._handlers["my_new_intent"] = self._handle_my_new_intent
   ...
   def _handle_my_new_intent(self, text: str) -> str:
       return tools.my_new_tool(param="...")
   ```

## Roadmap

- [ ] Repetición espaciada real (algoritmo tipo Anki/SM-2) para las flashcards
- [ ] Exportar progreso (hábitos, sesiones de estudio) a CSV
- [ ] Recordatorios de estudio programados
- [ ] Modelo de lenguaje local ligero para entender lenguaje natural libre,
      más allá de las reglas por palabras clave/patrones

## Licencia

MIT — ver [LICENSE](LICENSE).
