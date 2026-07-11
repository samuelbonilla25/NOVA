"""
main.py
-------
Interfaz de consola de Nova. Este módulo NO contiene lógica de IA:
solo el bucle input/print que conecta al usuario con la clase Agent.
"""

from agent import Agent
import prompts


def run() -> None:
    """Bucle principal de la consola."""
    agent = Agent()
    print(prompts.WELCOME_MESSAGE)

    while True:
        try:
            user_input = input("\nTú: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{prompts.GOODBYE_MESSAGE}")
            break

        if not user_input:
            continue

        if user_input.lower() in ("salir", "exit", "quit", "adiós", "adios"):
            print(prompts.GOODBYE_MESSAGE)
            break

        response = agent.respond(user_input)
        print(f"Nova: {response}")


if __name__ == "__main__":
    run()
