# Máster de IA: un modelo resume el informe para el responsable de ventas.
# Para usar OpenAI o Gemini, cambia solo este archivo y el nombre de la clave.
import os
from pathlib import Path

INFORME = Path(__file__).parent / "informe"
MODELO = "claude-haiku-5-5"


def pedir_resumen(informe):
    import anthropic

    cliente = anthropic.Anthropic()  # lee la clave de ANTHROPIC_API_KEY
    respuesta = cliente.messages.create(
        model=MODELO,
        max_tokens=4000,
        messages=[{"role": "user", "content":
                   "Resume en menos de 100 palabras este informe diario para el responsable de ventas. "
                   "Di qué tienda va mejor, cuál peor y qué conviene revisar. Usa solo estos datos:\n\n" + informe}],
    )
    return "".join(b.text for b in respuesta.content if b.type == "text")


if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("No hay clave ANTHROPIC_API_KEY: se omite el resumen.")
    else:
        resumen = pedir_resumen((INFORME / "informe.md").read_text(encoding="utf-8"))
        (INFORME / "resumen.md").write_text(resumen + "\n", encoding="utf-8")
        print(resumen)
