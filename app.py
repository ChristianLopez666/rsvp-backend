import os
import json
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app, origins=["https://leer.cohifis.com.mx", "https://*.rsvp-reader-171.pages.dev", "http://localhost:5173"])

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

@app.route("/questions", methods=["POST"])
def generate_questions():
    if not ANTHROPIC_API_KEY:
        return jsonify({"error": "API key not configured"}), 500

    data = request.get_json()
    if not data or "text" not in data:
        return jsonify({"error": "Missing text"}), 400

    text = data["text"][:800]

    prompt = f"""Eres un evaluador de comprensión lectora estricto.
Basándote ÚNICAMENTE en este fragmento de texto:

\"\"\"{text}\"\"\"

Genera exactamente 3 preguntas de opción múltiple para evaluar comprensión real del texto. Cada pregunta debe tener 4 opciones (A, B, C, D) donde solo una es correcta.

Responde SOLO con JSON válido, sin texto adicional, sin backticks, sin markdown:
{{"questions":[{{"q":"pregunta aquí","options":["A. opción","B. opción","C. opción","D. opción"],"answer":"A"}}]}}"""

    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "Content-Type": "application/json",
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01"
            },
            json={
                "model": "claude-haiku-4-5-20251001",
                "max_tokens": 1000,
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=20
        )
        result = response.json()
        raw = result["content"][0]["text"]
        clean = raw.replace("```json", "").replace("```", "").strip()
        questions = json.loads(clean)
        return jsonify(questions)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
