
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
import os

app = Flask(__name__)
CORS(app)

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    timeout=60.0,
    max_retries=1
)

MODEL = os.getenv("OPENAI_MODEL", "gpt-5.6-terra")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    consulta = data.get("consulta", "")

    if not isinstance(consulta, str) or not consulta.strip():
        return jsonify({
            "respuesta": "Por favor, escribe una consulta válida."
        })

    if len(consulta) > 4000:
        return jsonify({
            "respuesta": "La consulta no puede superar los 4000 caracteres."
        })

    try:
        resultado = client.chat.completions.create(
            model=MODEL,
            reasoning_effort="low",
            max_completion_tokens=2000,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Eres un asistente especializado en Derecho Penal "
                        "español y criminología, con finalidad educativa "
                        "e informativa. Analiza los hechos descritos "
                        "de forma objetiva, rigurosa e imparcial. "
                        "Estructura la respuesta en los siguientes apartados:\n"
                        "1. Análisis de los hechos.\n"
                        "2. Posible calificación jurídica.\n"
                        "3. Artículos del Código Penal aplicables.\n"
                        "4. Interpretación jurídica y requisitos del delito.\n"
                        "5. Ejemplo práctico.\n"
                        "6. Conclusión.\n"
                        "No inventes artículos, sentencias ni jurisprudencia. "
                        "Diferencia entre delitos, infracciones administrativas "
                        "y conductas no delictivas. "
                        "Si faltan datos, indica qué circunstancias "
                        "serían necesarias para determinar la calificación. "
                        "No afirmes haber verificado legislación vigente "
                        "si no has podido consultarla. "
                        "Remite al Código Penal oficial del BOE: "
                        "https://www.boe.es/buscar/act.php?id=BOE-A-1995-25444. "
                        "Recuerda que la respuesta es orientativa "
                        "y no sustituye la asistencia letrada."
                    )
                },
                {
                    "role": "user",
                    "content": consulta
                }
            ]
        )

        respuesta = resultado.choices[0].message.content

        return jsonify({
            "respuesta": respuesta or "No se ha podido generar una respuesta."
        })

    except Exception as e:
        app.logger.error("Error del asistente: %s", type(e).__name__)
        return jsonify({
            "respuesta": (
                "El Asistente Penal Crimval no está disponible "
                "temporalmente. Por favor, inténtalo más tarde."
            )
        })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
